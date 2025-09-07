using EventsAPI.DTOs.Companies;
using EventsAPI.Services;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize]
    public class CompaniesController : ControllerBase
    {
        private readonly ICompanyService _companyService;
        private readonly IRoleService _roleService;

        public CompaniesController(ICompanyService companyService,  IRoleService roleService)
        {
            _companyService = companyService;
            _roleService = roleService;
        }

        [HttpPost]
        public async Task<IActionResult> CreateCompany([FromBody] CreateCompanyDto createCompanyDto)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                var company = await _companyService.CreateCompanyAsync(createCompanyDto);
                return Ok(company);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPost("assign-manager/{companyId}/{managerId}")]
        public async Task<IActionResult> AssignManagerToCompany(Guid companyId, Guid managerId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }
                
                await _companyService.AssignManagerToCompanyAsync(companyId,  managerId);
                return Ok(new { message = "Менеджер привязан к компании" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet]
        public async Task<IActionResult> GetAllCompanies()
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail) && !await _roleService.IsUserManager(userEmail))
                {
                    return Forbid();
                }

                var companies = await _companyService.GetAllCompaniesAsync();
                return Ok(companies);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet("{companyId}")]
        public async Task<IActionResult> GetCompanyDetail(Guid companyId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }
                
                var company = await _companyService.GetCompanyDetailAsync(companyId);
                return Ok(company);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpDelete("managers/{managerId}")]
        public async Task<IActionResult> RemoveManagerFromCompany(Guid managerId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                if (!await _roleService.IsUserDeanery(userEmail))
                {
                    return Forbid();
                }

                await _companyService.RemoveManagerFromCompanyAsync(managerId);
                return Ok(new { message = "Менеджер отвязан от компании" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
    }
}