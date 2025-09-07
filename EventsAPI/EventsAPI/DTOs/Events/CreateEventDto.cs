using System.ComponentModel.DataAnnotations;

namespace EventsAPI.DTOs.Events
{
    public class CreateEventDto
    {
        [Required]
        [MaxLength(255)]
        public string Name { get; set; }

        public string? Description { get; set; }

        [Required]
        public DateTime DateTime { get; set; }

        [Required]
        [MaxLength(500)]
        public string Location { get; set; }

        [Required]
        public DateTime RegistrationDeadline { get; set; }
    }
}